# The FUTURE KIT: one look and one set of parts for every new game

Michal: "make sure that everything stays universal for future". So everything a second game could use lives here, once. TINY TEAM 2 (`tinyteam2/`) is the first game that uses it.

**See every piece: `shared/future/show.html`** (arrow keys, `1 2 3` = the light, `?q=low`, `?heroes=foxino`, `?s=kit`). It loads nothing from any game: if a piece works there, it works everywhere.

## The words come from the lesson
Michal: "whatever words or sentences I put in, it will still be okay". A learning game has no words of its own. The teacher types any words and sentences, `lesson.js` makes tasks of four shapes from them (pick one, build, match, share), `show.js` shows them.
```js
const C = makeCourse(parseLesson(text), { seed, can: show.can }), t = C.next('pick', { n: 3 });
show.sign(t.ask); t.give.map((g, i) => show.box(show.answer(t, i))); C.done(t, ok); show.full(t);
```
The test question for every new place: does it still work with `ice cream`, `I'm not tired.`, `Haltestelle`, with 3 words only, with 40 sentences and no single word? Typed lessons for it: `tests/lessons/`. To see it: `show.html?s=words&words=ice cream|under|I'm not tired.`

## The three rules
1. **A game chooses by numbers and names, never by copies.** Planet colour, light 1/2/3, ground tone, heroes, names, words: the game says them. No level name, no hero name, no colour of a planet and no address of a game stands in a file of this folder. The one exception is `heroes.js`: it is the table of the heroes.
2. **A shared file asks the game only through `host.js`.** The game says once `setGame(game)`; the kit reads it with `host()`. Light, kit, heroes and Bips also work with no game at all; what needs a solid world or events (`alive.js`, `gatekit.js`, `guide.js`, `scatter.js`, `wide.js`) works with `stand.js`.
3. **Files find their own models** with `new URL('./models/…?v=1', import.meta.url)`. Every address of a file in here carries `?v=N`, the same number everywhere.

## The look
Bright, clean, shiny space in full daylight: pearl shells, big rounded edges, one strong colour for each planet, a giant planet in the sky.
- **70 %** pearl and ground, **20 %** the strong colour, **10 %** glow. Dark only as a thin gap or a small window: it makes the pearl shine.
- **Not ours:** a white body with a black face plate and two blue oval eyes, signs or shapes of a console, characters, names, levels or music of other games.
- No letters, brands or flags in a model or a picture. Words come from the game.
- No live reflections. What shines is one small picture written in the shader; it costs no texture and no second drawing.

### Five materials
`material('shell' | 'colour' | 'dark' | 'metal' | 'glow', { color })`, and for the ground `'matt'`.

| name | what it is |
|---|---|
| shell | satin pearl, most of every picture |
| colour | the strong colour of the planet, same gloss |
| dark | smoked glass and rubber |
| metal | light and brushed |
| glow | lines and signs of light |
| matt | the ground. It stays dull so that the rest looks shiny |

For loose jobs: `soft` (a figure's skin and fur), `cloth`, `glass` (clear). In Blender the materials are named `F_Shell`, `F_Colour`, `F_Dark`, `F_Metal`, `F_Glow`, `F_Matt`, `F_Use`, `F_Way`, `F_Care`, without pictures and without baked light. `fit(gltf.scene)` puts them into the light.

A thing whose colour is a **word** in a task (red, blue …): `material('colour', { color, pure: 1 })`. It keeps its colour in every light.

### What the glow means
| | colour | meaning |
|---|---|---|
| `USE` | turquoise | you can use it |
| `WAY` | warm yellow | here is the way |
| `CARE` | magenta | be careful |

Nothing else glows in these three. On the page: white glass = read this, dark glass = how it stands, yellow button = go on, turquoise button = use it now (`glass.js`).

### Light
`LIGHTS` 1 = clear morning (the standard), 2 = high noon, 3 = rose afternoon. A game gives its planets names: `addDays({ 'my planet': { light: 2, strong: 0x18a058, ground: 0xe9d9cf } })`. Every other number of a light can be given too.

## Sizes (metres)
| | |
|---|---|
| a hero | 1.6 high, 0.68 wide for the solid world (`MOVE.r` 0.34). Runs 3.2 a second, jumps 1.25 high, hovers 0.6 s (`MOVE` in `phys.js`) |
| floors | tiles of 1, 2 and 4, `K.floor` makes any size from 1 x 1. y = the TOP, 0.5 thick |
| slides | 4 wide, the bottom of the channel = its place |
| word gate | 8 wide, 1 deep, 3.55 high, three doors of 2 |
| edges | rounded by 0.03 to 0.08 |
| directions | the way runs to +z, left is +x. A thing for the hands has its front at -z |

## Limits
| | High | Low |
|---|---|---|
| triangles in one picture, one lens | 100,000 | 45,000 |
| split screen, both halves together | 100,000 | 60,000 on average, 80,000 at the worst |
| one hero near / middle / far | 7,000 / 3,000 / 900 | the same |

- One kind of piece = one drawing (`makeKit`, `makeTiles`, `many`, `makeScatter`). A room of forms = one drawing (`forms.js`, `C.mesh()`).
- When a picture gets too full, `E.full` is set and every part takes its far form earlier, by itself.
- Everything is drawn once during the warm-up. Nothing new is built while somebody plays.

## What is here
| file | what it gives |
|---|---|
| `future.js` | light, sky, five materials, glowing tiles, `fit`, `dress` |
| `forms.js` | shapes made in code, a whole room = one drawing |
| `lesson.js` | any words and sentences become tasks; what was wrong comes back; no page, no pictures, runs in node |
| `show.js` | how a word or a sentence looks, everywhere the same: card, sign, box, ball, door, 1 to 90 letters, any language; its picture; its voice (a device without a working voice shows the word; on a phone that is on silent the word comes beside a lone loudspeaker at the second tap or after 8 seconds, so no question is ever impossible). Two lines for a new game: `show.full.under = '.your-card.on'` (the green sentence never lies on the next question) and `show.watch(draw)` if you paint labels yourself |
| `pics.js` | 1,660 everyday words with a picture (emoji, small drawings for colours, shapes, places, furniture); `picOf`, `hasPic`, a game adds its own with `usePics` |
| `lessonbook.js` | which words are played: the ready lessons and MY WORDS, a big field; kept in the browser, sent as a link |
| `tasktags.js` | a task as a card with its question, answers and pieces hung at the things of a place |
| `firstpage.js` | the first visit to a level: who you are and what you do, three small pictures, one GO |
| `mate.js` | whoever plays alone: the friend walks along by himself |
| `tests/words.html`, `tests/*.test.mjs` | all of it with nasty texts; thousands of tasks; devices whose voice is broken, silent or late |
| `glass.js` | panels and buttons of the page |
| `icons.js` | small pictures drawn in code |
| `kit.js` + `models/kit.glb` | platforms of any size, ramps, slides, rails, pipes, things (sizes: `models/kit.json`, `blender/tf-c/KIT.md`) |
| `seethrough.js` | big scenery that is not solid (gate, hill, tall plant) is left out of a player's picture while it stands between the lens and the hero; its shadow stays |
| `gatelife.js`, `gatekit.js` | the word gate that wakes, says yes and no, falls asleep; `thingLife` for button, lever, wheel, spring. The signs show words only to the one who chooses; for the one who reads the sentence they stay empty (never a "?"), the same in `wordpick.js` |
| `phys.js` | the solid world and the bodies in it: walk, jump, hover, slide, moving floors |
| `figs.js`, `acting.js`, `jets.js` | the two figures: steps, moves, feelings, light under the feet |
| `heroes.js` | **who** the two are: names, colours, faces |
| `jokes.js` | one small joke for whoever waits, a different one in every place (`joke: { a: 'juggle', b: 'pancake' }` in the level); the friend looks on and claps |
| `herofig.js`, `hero.js` + `models/heroes.glb` | the body VOLT and PIX share: any colour, thin line round it, faces |
| `touch.js` + `models/touch.glb` | both hands on wheel, lever, key, tray, handle |
| `models/gadgets.glb` + `.json` | gadgets for one hand, and all numbers of the hands |
| `bips.js` + `models/bips.glb` | small helpers that live by themselves |
| `alive.js`, `alivemore.js` + `models/alive.glb` | belts, cooks, doors, lamps, signs, floating things, a roof that opens, no weight |
| `scatter.js`, `crumbs.js` | hundreds of small things that roll away |
| `zip.js`, `fold.js` | two halves of the ground that a slider closes; a floor that folds up along its middle, so each player's wall is his floor |
| `sealight.js`, `bubbles.js` | light painted under water (a creeping net, the bright roof of the water, rays that swing); bubbles in one drawing, from a crumb of air to one that holds a figure |
| `song.js` | a small orchestra of five notes that fit in every order: pipes, a deep voice that answers, a funny wrong one, a chord at the end |
| `turned.js` | a world whose halves are turned in the picture (folding sheet, somebody under the floor): lens, figures, things, shadows |
| `flip.js` | a floor with two sides: one on top, the other on the underside, each upright in his own picture |
| `ride.js` | ground that belongs to a moving thing (the back of a whale, a boat, a hand): one stands, jumps and carries on it as on the ground, also over the net. Who only stands on a fixed place of a fast thing (a seat, a train): `p.held = p.ride = true` and set `p.pos` in every step; `ride` keeps his body exactly on that place |
| `handsign.js` | the small hand over the thing GRAB would take (it makes room for word labels by itself: see `labels.js`) |
| `wide.js` | the great moment: one wide lens for both |
| `fireworks.js` | fireworks for a big moment: ball, ring, star or willow, up to 14 rockets at once, every spark in one drawing of points (no triangles). Best before a dark sky, readable before a bright one |
| `aurora.js` | northern lights, as far away as the stars, one drawing |
| `many.js` | hundreds of posts, tiles, fences and signs of a model as few drawings: near and far form, every half of the picture pays only for what it sees, also upside down |
| `rail.js` | a beam made from one line: straight, bend, climb, loop, gap, points that swing; both sides are equal. `at(metres, side)` = place and turn for whatever runs on it |
| `gecko.js` + `models/gecko.glb` | a gecko train: three parts on any rail, each on top or underneath; blinks, licks its eye, looks, sneezes and lets its tail go |
| `towers.js` + `models/rails.glb` | a whole city as a background: near towers as instances, the city of the other one as one light mesh. In the same model: stations, floors for the underside, hoops, fences, a bridge, perches |
| `giant.js` + `models/giant.glb`, `giant.json` | a sleeping giant, 30 m high: he breathes, snores, sneezes, dreams, wakes, waves; `G.ground(id)` = the places on him one can stand on; the cord of his lamp (`makeCord`); steps of jelly (`jellyBeat`). In the same model: nuts, cogs, pencils, a spanner, bellows, a workbench for people who are very small |
| `canyon.js`, `traffic.js` | a canyon made from the same kind of line as `rail.js`: walls with ledges, lines of light, mist on the ground, everything beside the way (`dress`); cars, buses, lorries and a slow snail that fly beside the way, make room and hoot. The pieces are in `tinyteam2/models/neon.glb` |
| `moth.js` | a glider for two that loves light: it leans, flaps, shakes itself, hugs a lamp, sleeps. In the same model |
| `grump.js` | a grumpy clock with a face: his hands are his moustache, he shows any time and 'feels' many things (`tinyteam2/models/clock.glb`) |
| `wordpick.js` | a question WITHOUT a gate: three things of the place carry the three words (laces, buttons, lamps), one reads the sentence, the other one takes the right thing. Points, first try, wrong tries and repeats are those of the word gate. It needs a game that has questions (`G._question`, `G._answer`, `G.card`, `G.sign`: `tinyteam2/play.js`) |
| `stops.js` | the road of stops on the page: every level as a small round sign, open, new, locked, soon, with its stars; a touch goes there |
| `ways.js`, `waypeer.js` | two phones meet by a 6-number code in every network: direct line, two public message servers and port 443 at once; the quickest one carries the game and is left when it becomes slow. `waypeer.js` = the same words as PeerJS (`new WayPeer(id)`, `connect`, `on('data')`) plus `on('waiting')` = the friend's phone sleeps: keep calling, never say "wrong code". Never `new Peer` alone, it finds nobody in another network. The servers are public: no typed names; everything that arrives is checked and only ever set as text |
| `labels.js` | keeps the word labels of `tasktags.js` and `wordpick.js` apart: they never cover each other. (With `tasktags.js` a label right before the lens stays small, too: a row at most 4.8 % of the picture height, 8 % on a phone on its side.) Whoever uses one of the two has it, nothing to call. One thing the game says once: `ROOF.of = (cam) => ({ top, x, y })`, how far down its card reaches, then no label stands behind the card (`tinyteam2/levels/calm.js` does it); without it they only stay inside the picture. It also keeps the hand of `handsign.js` off the words: the hand goes under the label it would cover, or to its edge. For that the hand has to be a direct child of the scene (`scene.add(H.o)`) and be there before the first label is drawn |
| `guide.js` | arrows of light to the next thing to do |
| `guide.js`, option `doors` | `doors: () => [g.T]` for every word gate one has to pass: the arrows lead round and through its open door. Without it (and without own `links`) they run straight on, and a child who leans on a shut door never gets through |
| `eye.js` | a question opens and its answers are not in the picture: his lens turns to them, and he has it back as soon as he touches it. An upright phone sees only 36 degrees: stand further back (`G.view.dist`) and look higher (`pitch`), so that signs stand under the cards, not behind them. `makeUnder()` measures the cards that are really on the screen and gives that `pitch`, for any size and any length of sentence |
| `teach.js` | the teacher of the first visit: one step at a time, a hand on the stick or the button that glows, an arrow to the goal; the words come from the lesson (`ask`) |
| `tests/learn.test.mjs` | counts how often and in how many ways every word of a lesson comes on the whole way |
| `space.js`, `drift.js`, `pieces.js` + `models/van.glb`, `nest.glb` | van, mother whale, rings, stars, post boxes; clouds and stones; big models that lie far away |
| `packed.js`, `pack.cjs` | models come packed over the net (6 MB become 2.4). After every new or changed model: `node shared/future/pack.cjs` |
| `host.js` | how the kit asks the game |
| `stand.js` | the smallest game the kit can stand in |

Every file explains itself in its first lines.

## You can use these too
The kits of the planets of TINY TEAM 2. They are made of the same five materials, so in another light and with another strong colour they belong to another world. All of them on one sheet with name, size and triangles: **`tests/pieces.jpg`**. Any other model in the same way: `tests/pieces.html?url=/tinyteam2/models/ocean.glb` (more than one with a comma, `&strong=18a058`, `&light=3`).

| model | made for | what else it is good for |
|---|---|---|
| `models/rails.glb` + `gecko.glb` | SKY RAIL CITY | any train, lift or roller coaster; four towers and a grove for every skyline |
| `models/giant.glb` | GIANT'S WORKSHOP | everything where the players are small: nuts, cogs, spools, pencils, coat buttons, jelly steps, a round room, bellows, string of lamps |
| `tinyteam2/models/ocean.glb` | BUBBLE OCEAN | under water, a beach, an aquarium: four terraces, corals, kelp, shells, a whale, a fish, a crab, a jellyfish, a small boat; the pipes make music with `song.js` |
| `tinyteam2/models/parcels.glb` | CARGO MOON | a post office, a harbour, a toy shop: parcels in all sizes, crane, belt, shelves, scan gate, stamp, buggy, and the floor of cardboard for `fold.js` |
| `tinyteam2/models/hotcold.glb` | HOT & COLD | any land that is warm or cold: mesas, volcanoes, pools, falls, geysers, each piece in both kinds; the ground for `zip.js` |
| `tinyteam2/models/neon.glb` | NEON CANYON | a town at night, a race, a flight: the moth, four vehicles, rings, lamps, rocks, everything for `canyon.js` |
| `tinyteam2/models/clock.glb`, `clockset.glb`, `clockside.glb` | THE GRUMPY CLOCKWORK | an old clock, a theatre, a fair: the clock with a face, a book, a stand, a box, a tower, cogs, a cuckoo clock |
| `tinyteam2/models/diner.glb` | SPACE DINER | a restaurant, a kitchen, a shop: counters that bend, bar, stools, belts, cooker, drawers, signs |

`loadKit({ url: new URL('…/ocean.glb?v=1', import.meta.url).href, low, accent, ground })` makes a kit of any of them: one kind of piece = one drawing. When a second game takes a model that lies in `tinyteam2/models/`, move it with `git mv` to `models/` in here, together with its `.json`: a game never fetches from the folder of another game.

## A new game in ten lines
This page works as it stands (save it as `mygame/index.html`, arrow keys and space):
```html
<!doctype html><meta charset="utf-8"><style>html,body{margin:0;height:100%;overflow:hidden}canvas{width:100%;height:100%;display:block}</style>
<canvas id="gl"></canvas>
<script type="module">
import { makeStage } from '/sports/toy/toystage.js?v=2';      import { addDays, makeDay } from '/shared/future/future.js?v=1';
import { loadKit } from '/shared/future/kit.js?v=1';          import { makeFigures } from '/shared/future/figs.js?v=1';
import { PAIR } from '/shared/future/heroes.js?v=1';          import { makeStand } from '/shared/future/stand.js?v=1';

addDays({ 'my planet': { light: 2, strong: 0x18a058 } });                                                                    // 1  its planet: a light and a strong colour
const E = makeStage({ shadow: 17, far: 340, fov: 44 }), low = E.low, scene = E.scene; E.camera.layers.enableAll();           // 2  picture, lens, High and Low
const DAY = makeDay(E, { low, who: [PAIR.a.paint, PAIR.b.paint] }); DAY.open('my planet', { turn: 180, planet: [27, 21] });  // 3  light and sky
const [K, FIG] = await Promise.all([loadKit({ low, accent: DAY.def.strong }), makeFigures({ E, low })]);                     // 4  platforms and heroes
const GAME = makeStand({ E, root: scene }), { G, P } = GAME;                                                                 // 5  solid world, two players, clock (calls setGame)
K.floor({ z: 6, w: 10, d: 20, way: 0 }); G.box({ y: -0.5, z: 6, w: 10, d: 20, h: 0.5 });                                     // 6  what one sees, what one stands on
scene.add(K.done(), FIG.a.root, FIG.b.root);                                                                                 // 7
const key = {}, on = (n) => (key[n] ? 1 : 0); onkeydown = onkeyup = (e) => { key[e.code] = e.type === 'keydown'; if (key.Space && P.a.ground) G.launch('a', 1.3); };
E.run((dt) => {
  GAME.step(dt, { a: { x: on('ArrowLeft') - on('ArrowRight'), z: on('ArrowUp') - on('ArrowDown') } });                       // 8  who wants to go where
  E.cam(P.a.pos.clone().add({ x: 0, y: 4, z: -7 }), P.a.pos.clone().add({ x: 0, y: 1, z: 1 }), 6);                           // 9  the lens
  DAY.update(dt, [P.a.pos, P.b.pos]); K.update(dt, [P.a.pos, P.b.pos], [E.camera]); GAME.draw(dt, FIG); for (const w of ['a', 'b']) FIG[w].choose(E.camera);   // 10
});
</script>
```
`stand.js` is for the first evening. A game with levels, two devices and a split screen has its own core and calls `setGame(…)` itself: the first lines of `host.js` say what the kit reads. How TINY TEAM 2 does it: `tinyteam2/core.js`, its planets `tinyteam2/days.js`.

## A new pair of heroes
Only other colours or names, same body: one entry in `HEROES` (`heroes.js`), nothing else.
```js
forest: { a: { name: 'OAK', body: 'hero', model: MODEL, line: 0x18c95a, paint: 0x18a04a, glow: 0x9affc0, css: '#18a04a', marks: 'halo', eyes: 'calm', icon: 'robot halo #18a04a', face: at('./faces/head-oak.webp?v=1'), seat: [0, -0.08, 0.08] }, b: { … } },
```
A new body:
1. **One GLB** with the joints of `models/heroes.glb` (Root, Hips, Spine, Chest, Neck, Head, then for L and R: Shoulder, Arm, Fore, Wrist, Hand, Fingers, Tips, Thumb, Thigh, Shin, Foot) and the same place of every joint, 1.6 m high. Then every move, gadget, seat and hold fits without a new number.
2. Meshes `Body`, `Lines`, `Jets`, each also as `_LOD1` and `_LOD2` (about 7,000 / 3,000 / 900 triangles with everything on), and `Face_calm`, `Face_happy`, `Face_surprised`, `Face_sad`, `Face_cross`, `Face_dizzy`, `Face_stars`, `Face_wink`, `Face_asleep`. Marks on the head: `Fins`, `Halo` or your own names (list NAMES in `hero.js`).
3. **One entry** in `HEROES`, a small picture of each head in `faces/`.
4. Look: `show.html?heroes=forest`, stations Heroes, Gadgets, Both hands, Space.

A game takes a pair with `usePair('forest')` before it makes its page and its figures. Without that it gets the pair of the address (`?heroes=…`), else VOLT and PIX. In every text write `{a}` `{b}`, in capitals `{A}` `{B}`: `named(text)` puts the names in.

VOLT and PIX: two white robots, one with a red line, one with a blue one. Red and blue are only their lines, jets and things, never a large area of a level.

## Before you publish
- `show.html`: every station, High and Low, `SHOW.err` is empty, no address of a game in the network list.
- Numbers and lists (from the folder of your worktree):
  - `node "<night>/tools/ttbump.cjs" <tag> tinyteam2` raises `?v=` over `tinyteam2/` **and** `shared/future/` together, one number for each file, and also in other games that use the kit
  - `node tinyteam2/tests/ahead.cjs` writes the list of files the start page fetches ahead, and packs the models (`node shared/future/pack.cjs`: every `X.glb` gets a twin `X.glb.bin`, the same bytes with gzip). A page that has `import '/shared/future/packed.js?v=1'` gets the small ones, all others the plain GLB
  - `node "<night>/tools/relcheck.cjs" <list of files>` stops when a file has two numbers, is missing, has no `?v=`, or when a shared file asks for something of a game
- A change in here changes **every** game that uses the kit. Look at the others too.
- `show.html`, `tests/` and all `.md` files stay out of the release (`release.sh` does it).

## Not in here, on purpose
- `/sports/toy/` (stage, blobs, toy parts): older and also used by the sports, it stays where it is. The kit uses its `toystage.js`.
- What belongs to one game: its page, map, planets, level texts, rules, net play.
