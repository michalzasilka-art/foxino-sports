# Planet 3, CARGO MOON: two ideas for the wall that becomes the floor (Blender C, 23 Dec 2026)
Decided by the lead: A is the level, B is the first and the last picture. The fine kit: NEXT.md. One change since this page: the whole sheet has one angle, there is no `bend` piece. Picture: `1-cargo-moon-two-ideas.jpg` (left idea A, right idea B; row 1 = the wide picture, row 2 = split screen, row 3 = how it works and the two helpers, row 4 = the end).
Only rough pieces: `rough.py` builds them, `scenes.js` puts them together with the platform kit, `page-start.js` starts them in the picture page of planet 2. Nothing of it is in tinyteam2/models.

## A: THE FOLDING BOX
The whole level is one big sheet of cardboard, cut out and ready to be folded. The line between the two halves of the screen is its fold.
- It starts flat, like every level. Then each side stands up by 45 degrees: 90 degrees between the two. Now Rob walks on the wall of Foxino, and Foxino on the wall of Rob. Each half of the screen stays upright for its own player.
- While it folds, every loose parcel slides down into the fold. The arrows on the parcels and on the cardboard show where up was.
- The friendly helper: a SNAIL whose shell is a roll of tape. It crawls in the fold, looks back at the two with its stalk eyes, and its tape (lit edges = the way) holds the box together. Every solved task folds and tapes the next 16 m.
- The word gate stands upright on a platform over the fold (in the picture 6 m up), so it leans the same way for both.
- The end: the last flaps close, the box is a real parcel with a heart on it and flies to the blue home planet. The two and the snail ride on top.

## B: THE PARCEL MOON
The moon itself is one giant parcel, a cube with round edges, 30 m wide. The tape of the snail is the road, and it goes over the edges.
- Walk over an edge and down has turned by 90 degrees: the wall is the new floor, and behind the edge the home planet rises.
- Parcels pour over the edge beside the road like a waterfall (700 in the picture).
- The end: the lid opens, light comes out, all parcels fly home at once (1,500 in the picture).

## What I would do
**A for the level, B for the first and the last picture**, the same answer as on planet 2:
- In A the turned gravity is there all the time and both see it in every second. In B it only happens at an edge, and on a face the level looks like any other.
- A needs no new physics (next part). B needs a real change of down for each player.
- From the van one sees B: the cube with cranes, one road of tape. Inside it is A. At the end the box of A is shut, the lens flies up, the lid of the moon opens and the parcels fly.
The seven lost puzzle pieces, "It is under the red car", the scanner lamp and the magnet crane all stay as planned.

## For the engine (Coder 2): the physics can stay flat
I built A like this in the picture page: everything on a side has normal flat places (x, y, z, up is y). Only the group of that side is turned round the z axis at x = 0, by +45 degrees (left, +x, Foxino) or -45 degrees (right, Rob).
- So walking, jumping, `floor()` and falling parcels run in the flat level. Only the drawing, the lens and the sound places are turned.
- The lens of each half: eye, target and up are turned by the same angle. In code: `ON(side, [x, y, z], angle)` and `PAIR(...)`.
- In the one wide picture the lens is upright and the two lean towards each other, 45 degrees each.
- Things that cross the fold need care: throwing, a rope, a hand for the other. At x = 0 both sides have the same place, so meeting at the fold works. Further out, a straight line in the flat level is a bent line in the picture: let the thing fly in the turned world and put it into the flat place of the other when it lands.
- A piece between flat and folded is `bend-l/-r` (16 m, twisted). The players should not stand on it while it matters: a bridge or a jump over it is better.

## For the English
With two ups, "under" can be wrong for one of the two. Rule: a sentence is always true in the picture of the player who has to act. "Between" and "behind" are safe for both, "under" and "on" only for things on the player's own side.

## Not tested
These are pictures, nobody has played it. Open: does a child stay well while a side stands up (I would fold slowly, 2 to 3 seconds, and only while both stand still), and is a snail between the two in the way of the lens.

## Triangles (High)
| | whole picture, with both figures | without the figures |
|---|---|---|
| A, wide | 50,744 | 24,530 |
| A, split screen | 99,389 | 46,686 |
| B, wide with 700 falling parcels | 52,126 | 25,759 |
| B, split screen | 83,234 (260 falling parcels) | 46,168 (700 falling parcels) |
| B, the end with 1,500 parcels | 33,510 | 33,510 (no figures in it) |

- The split screen of A is only just under 100,000, and here Foxino still wears his full body. The real kit must be lighter: far forms for snail, crane and heaps.
- Drawings (calls) are too many: up to 272 in one view of A, because each heap has several colours as separate meshes. In the real kit every parcel is a copy of one of a few shapes.
- A small parcel has 18 triangles, so 1,000 cost 18,000. "Thousands" at the same time only in the great moment; in the level about 300 in sight, and more as hills.
- Low is not measured, there are no far forms yet.

## Colours (as in the pictures)
cardboard F6EAD2 · parcel F8D09A · edge of the cardboard E3AD72, B77A45 · lemon FFE01C, FFCF10 · milk white, a little red F4553F, one blue 4A8AF2 and one green 53C06C in about thirty · snail: peach FFB596, FF9478 · magnet red with turquoise tips (turquoise = one can use it)

## Sky (numbers for PLANETS.cargo)
diner2 (light 2) without its ringed planet and moons. Changed: sun FFFAF0, 2.55 strong, 180 degrees, 66 high (behind the players: both sides of the box get light) · shade C2C8FF above, FFF0D4 below, so that the lemon does not turn green. New: the home planet, 11 degrees wide to each side, straight ahead, 17 high, blue with green land and clouds, painted once on a small picture (not a real map). In B the sky, the sun and the home planet must turn with the face; in the picture I moved them by hand.
