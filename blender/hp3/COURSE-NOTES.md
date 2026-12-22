# HALFPIPE EXTREME: the course, version 2 (Coder 4, 23 Dec 2026)

**APPROVED by the lead, 22 Dec 2026, 21:22** (version 1.1: order, features, flights, the 17 questions, the light zones). Build on it. From now on every change gets a new number and a line under Changes.

**2, 23 Dec 2026** (Michal: "make the URamps max 3 questions long"): the pipe has THREE hits instead of five: 4, 5 and 6 m over the lip, at 971, 999 and 1028. The run has 15 questions: Q1 to Q10 as before, the pipe Q11 to Q13, the big air Q14 + Q15 (the jump is called `q14`). The pipe is 60 m shorter: its straight part goes from 950 to 1060 (110 m), it ends at 1068 (before: 1128). Everything behind it (scaffold, kicker, rings, bridge, landing, finish, podium, bends) stands exactly 60 m further up the course: s in version 2 = s in version 1.2 minus 60. Nothing before s 928 moved in s, d, x or z; seen from the finish (y = 0) everything there stands 18 m lower, `T.y(s)` gives the right height as always. Masts: seven, 950 to 1046.

**1.2, 21:26:** (1) The way into the pipe is one long S: he rides up the left wall and then across to the first lip on the right. For that the five lips of the pipe lie 16 m later (973, 1000, 1027, 1056, 1086); the pipe itself, its ends, the scaffold and everything after stay. (2) The floodlight masts stand BEHIND the stands: |d| 23, 29 m high, places in `masts`. (3) Long soft rolls of snow between the pieces (`rolls`): the snow there is up to 0.7 m higher. No piece on the course stands on a roll; pieces BESIDE the course get their height from the file as before.

**1.1, 21:00:** the valleys between two banks are soft (the snow there moved up or down by 0.9 m at most: s 316-326, 398-410, 474-490, 575-585, 672-690, 770-780, 844-858), the banks begin 3 m later behind a landing, the rail and the train stand 1.6 m higher. No line, no lip, no landing, no flight and no other piece moved.

Files in this folder: `COURSE.json` (all numbers), `course-grey.glb` (the course as a grey model, everything in its place), `course-map.png` (the map), `hp3_course.py` (the maths for Blender's Python, no bpy needed). Source: branch `hp3/c4`, `blender/hp3/`. The game rides exactly these numbers. Nobody types a height or a place by hand: ask the file.

**Places.** `s` = metres along the middle line seen from above, `d` = metres to his RIGHT (left is negative), heights in metres. Game (x, y, z) = Blender (x, −z, y). The finish lies at height 0, the summit at 522 m.

**How a piece is modelled.** At the origin, 1 unit = 1 m. A piece ON the course: he rides towards Blender −Y (game +Z), his right is −X. A piece BESIDE the course: its front looks towards Blender −Y; the code turns it to the course. Origin on the ground (or where the table says). Upright; the code never tilts a piece with the slope: a piece on a 40 degree slope needs a foot that goes 2 m into the hill.

## The ride

| s | what | numbers |
|---|---|---|
| −9 | **Helicopter.** The four stand on its skid, 3.4 m over the ridge | start.slots |
| 14 → 34 | **The cornice.** Off the edge into the face, no question | 23 m down, 1.65 s |
| 34 .. 96 | **The face.** 45 degrees, deep powder, the avalanche cracks behind him | moments.avalanche |
| 120 → 154 | **Q1 CLIFF DROP** 9 m of rock | 26 m down, 2.0 s |
| 200 → 231 | **Q2 THE TOWERS** between two rock towers, 8.4 m apart | 1.8 s |
| 276 → 308 | **Q3 THE CREVASSE** 14 m wide, 18 m deep | 1.9 s |
| 354 → 389 | **Q4 THE FALLEN GIANT** a trunk over the river: hop, 24 m of slide, hop | rail 358.5 .. 382.5 |
| 436 → 470 | **Q5 RIVER GAP** 16 m of river, the frozen waterfall on his left | 2.0 s |
| 506 .. 566 | **The snow tunnel**, **Q6** on the steel bar inside; the avalanche rolls over it into the gorge | rail 524 .. 550 |
| 614 .. 634 | up the snow bank onto the first farmhouse | roofs house-a |
| 634 → 663 | **Q7 ROOF TO ROOF** over the street, onto the second roof | 1.7 s |
| 722 → 757 | **Q8 CHURCH STEPS** the long handrail | rail 726 .. 751 |
| 806 → 841 | **Q9 OVER THE TRAIN** the red train runs under him, 6.8 m of air over it | 2.1 s |
| 890 → 924 | **Q10 THE LAST ROOF** off a kicker on the third roof | 22 m down, 2.15 s |
| 928 .. 1068 | **The pipe**, walls 7 m. **Q11, Q12, Q13** at 971, 999, 1028: 4, 5, 6 m over the lip | pipe.hits |
| 1076 .. 1140 | **The scaffold**, 14 m high at its end | scaffold |
| 1140 → 1190 | **Q14 + Q15 BIG AIR** 50 m, 11 m high, two rings of light, the crowd bridge below | 3.0 s |
| 1230 | **Finish**, he stops at 1256 | finish |

Light: evening gold to s 318, blue hour from 606, floodlit night from 926. Speed 17 to 20 m/s, on the face 76 km/h along the slope.

**The flights** are in the file (`C.flight('q9')`, green bands in the grey model). In the air the question is open and the ride goes in slow motion: about 1.5 to 7 seconds are spent looking at your piece from the air. So the pieces he flies over are the ones that need the most work: crevasse, trunk and river, second river, street, steps, train, big air.

## What he sees

The camera is 4.5 m behind and 1.6 m over him, 62 to 74 degrees. On the snow the first 12 m beside the course fill most of the picture, the ground right in front of him most of the rest. In a flight Coder 5 swings it to one side (`jumps[].view`, `room` = how much free air there is left and right): **what stands inside `room` hides him.** The picture is upright on a phone, so height counts more than width.

- Under 1 m high: from 0.15 m beside the course. Trunks, posts, walls: from 0.6 m. Crowns: 0.3 m, 1.6 m to 5 m over the snow. Things that whip past at 0.6 m make the speed: use that, everywhere.
- Inside of a bend (`keepOut.bends`): nothing over 1.4 m within 2.2 m.
- `keepOut.boxes`: his flights with the camera. Only the pieces of that jump go in, under his flight or outside `room`.
- `C.blocked(s, d, r, top, bottom)` answers all of it; `C.check_layout(items, sizes)` a whole list. A tree is asked twice: trunk and crown.

## Who draws what

**The code** draws the ridden snow with its edges, the hill beside it (to 110 m), the snow ramps and banks, the walls of the pipe, water, trees and rocks from the lanes' kits (instanced), light, avalanche, spray. **The lanes** give the pieces in `sets` with their places, sizes and origins; each piece says what belongs to it. The ridden tops (roofs, trunk, rails, kickers) must lie at the heights in the file, at most 3 cm off: he slides on them. Where the code draws snow (roofs: 6.4 m wide in the middle, ramps), stay 4 cm below it.

Triangles, in all steps together what one frame may hold: any frame at most 85,000 on High with two players, the four riders take up to 32,000 of it. So for the pieces: part 1 about 15,000 in view, part 2 about 18,000, part 3 about 24,000 (houses share walls, windows and roofs), part 4 about 14,000, part 5 about 18,000. One piece at most 5,000 near, with a light step (30 %) from 40 m on. One material per piece, vertex colours, windows and lamps in a second one named `Glow`.

## Michal's wishes that stay in force

Seen from behind and always in the middle; only the Austrian Alps; the question opens when he jumps, not before; the panel high up; only the total score; believable tricks, on rails too; a natural way into the pipe; the pipe is snow, not ice; a slim course; deep forest; colour on the snow before a jump at most 2.5 m; smooth, not low poly; bent knees; nobody is hurt; no brands, no words, no flags.

## Changes

v1: the first course.
v1.1 (21:00): soft valleys, banks 3 m later, rail and train 1.6 m higher.
v1.2 (21:26): longer way into the pipe (five lips 16 m later), masts behind the stands, rolls of snow between the pieces.
v2 (23 Dec 2026): three hits in the pipe, 15 questions, everything behind the pipe 60 m further up.
