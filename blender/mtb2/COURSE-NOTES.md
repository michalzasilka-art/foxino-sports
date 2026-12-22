# MOUNTAIN BIKE EXTREME: course version 5 (C2, 22 Dec 2026): how the lanes use it

**Version 5 is a new course. World places of version 4 are wrong now; places by s and d only fit where this list says so.** `COURSE.json`, `course-grey.glb` and `mtb_course.py` belong together: take all three again. Version 4 lies in `old-v4/`. The direction is `../MTB-EXTREME.md`: wild, heavy, fast; no cute things, no animals, no blood, no words on anything.
Source: `blender/mtb2/course.cjs` on branch `mtb2/c2`. Every change from here on gets a new version number and a message to you.

## Places
- **s** = metres along the middle of the trail (0 = start gate, finish gate 1679, he stops at 1709). **d** = metres to the RIGHT as he rides. Game (x, y, z) = Blender (x, -z, y). The line falls from 221 m to about 0.
- `C = Course('.../COURSE.json')`: `C.place(s, d)`, `C.on_trail(s, d)`, `C.turn(s, d)`, `C.hw(s)`, `C.half_all(s)`, `C.brook_at(s, d)`, `C.blocked(...)`, `C.check_layout(list, sizes)` as before. The check must come back empty.
- Parts: The Drop-In -40..356 · The Pine Walls 356..819 · The Gorge 819..1202 · The Final Descent 1202..1754.

| what | s | what it is |
|---|---|---|
| start tower | -14..16 | platform 13 m over the forest floor, 40 degree roll-in |
| falling tree | 56 | hinge at d -11, falls while he rides 14..47, 3.6 m free under it |
| Q1 | lip 114 | gap over the forest road, 14 m wide, 3.8 m down |
| Q2 fork | split 208 | |
| Q3 | lip 326 | off a cliff edge, 4.6 m |
| three berms | 360..415 | walls up to 45 degrees |
| hollow trunk | about 426 | |
| Q4 | lip 488 | over broken stumps |
| Q5 fork | split 584 | |
| Q6 | lip 702 | root drop, 3.4 m |
| Q7 | lip 785 | over two fallen giants |
| rock garden | 824..846 | |
| breaking bridge | 851..885 | 6 pieces, 7.5 m high, each falls when he is 7 m past it |
| Q8 | lip 941 | rock ramp |
| Q9 fork | split 1043 | ledge / cable bridge / through the water |
| Q10 | lip 1161 | the gorge: 18 m wide, 12 m deep, 33 m of flight |
| steep chute | 1206..1240 | |
| Q11 | lip 1298 | double |
| Q12 fork | split 1397 | |
| wall ride | 1463..1486 | up to 54 degrees, then Q13 (lip 1515), a step-up of 3.8 m |
| Q14 | lip 1601 | the monster: ramp 24 m long and 9 m high, 50 m of flight over a lake, two rings |

Exact numbers: `jumps[]` (ramp, right.D/T, landS, cliff), `forks[]`, `voids`, `decks`, `moments`, `garden`, `chute`, `wall`. **Your job with sizes, origin and node names is in `sets`** (lane A to D).

## The four moments (`moments`)
drop · tree · bridge · monster. They never hit anybody, whatever he answers. In the game today they are code-made stand-ins (`mtb2world.js`: `moments()`, `momentsReset()`); your model takes the stand-in's place.
- **FallingTree**: stands upright in the file, origin = the hinge at the foot of the trunk. The code turns it down.
- **Bridge_0 .. Bridge_5**: each piece with its own trestle, 5.67 m long, origin in its middle on the ridden surface, riding direction as in all set pieces.

## Who puts what where
- **The code** builds the ground, the trail with its earth banks, race tape and stakes, roots across the trail, ridden planks, water, the road's surface, haze and sky, and it PLACES the rows of trees and plants. Blender C delivers pieces, not a forest layout.
- **You** build the set pieces, modelled once at the origin. Special places go into `layout-<part>.json`: `{ "piece", "s", "d", "up", "turn", "scale" }`, never x, y, z.
- Names: `piece`, `piece_LOD1`, `piece_LOD2` (close up to 24 m, middle up to 58 m, far).

## Triangles
Measured in the simulator with today's stand-ins and without riders: at most 36k upright on High. Before the haze came nearer it was 47.6k sideways and 31k on Low, so today's numbers there are lower. The riders take about 37k on High. The limit is 85k High and 65k Low for everything together. So all set pieces in ONE view may add about 8k on High and 4k on Low:
start tower 3k · falling tree 1.5k · road edge, cliff, root drop 800 each · hollow trunk 2.5k · stumps, giants 900 each · rock garden 1.5k · bridge 6 x 350 · rock ramp 1.2k · gorge walls 2k · waterfall 800 · cable bridge 700 · wall ride 1.5k · step-up 400 · monster ramp 2.5k · each ring 500 · finish 3k together · fork kicker 200 (16 of them) · fork gate 350 each · far mountains 1.5k for the whole ring.

## What he sees
- Low lens, about 4 m behind him, 62 to 74 degrees, 17 to 23 m/s. In the jumps the lens swings to his SIDE and hangs there up to 9 seconds in slow motion: what lies under and behind a jump, seen from the side, is looked at longest.
- A phone shows 4 m left and right of the trail 20 m ahead, 8.5 m at 40 m. Things to be noticed stand at |d| 4 to 8.
- Trail 3.3 m wide (4.5 m at jumps and splits), earth bank 0.75 m wide and 0.36 m high on each side. Trunks from 0.7 m outside it, crowns 0.5 m, on the outer side of a bend 1 m, on the inner side nothing high within 2.6 m (`keepOut`).
- Keep the air over jumps empty (`keepOut.boxes`), and 8 m behind every landing free of things on the trail.
- Ridden tops follow `features[].profile` to 3 cm. The last 0.35 m of every ramp is the coral hazard edge.
