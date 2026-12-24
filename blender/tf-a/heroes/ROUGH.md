# VOLT (red) and PIX (blue): three rough designs of the pair

(The choice: head of 3 on the body of 1. The finished model: `HEROES.md`)

Sheet: `2-heroes-three-designs.jpg` (notes, tinyteam/future/a/heroes/). Rough pieces, 23 Dec 2026, Blender A. Nothing here is a finished model.

| | Head | Body | How one tells them apart without colour |
|---|---|---|---|
| **1 PEBBLE** | round, smooth, wide window | round shells, small belt line | VOLT two short fins that lean back · PIX a ring on a short stem |
| **2 PILOT** | soft box, a window that runs round the head like goggles | broad shoulders, chest plate, pack on the back | VOLT fins at the sides · PIX a ring round the top of the head |
| **3 HOOD** | a hood with a thick rim, the window sits deep in it | short jacket, wide sleeves, trousers like bells | VOLT fins · PIX a ring that leans on the back of the hood |

The same in all three: VOLT wears a full disc on chest and shoulders, PIX a ring. Eyes of VOLT: soft squares, of PIX: round.

**My advice: the head of 3 on the body of 1** (last row of the sheet).
- The hood with the deep window is the furthest away from Astro Bot. Design 1 is the nearest to him (white, round head, wide dark window, two light eyes), most of all PIX. I would not take the head of 1.
- The jacket of 3 has a stiff hem on the hips: when they sit in the van or tuck in the air, the thighs go through it. The body of 1 has no hem.
- 2 looks most like a machine, but broad white armour with a visor can remind of soldiers from a known film.

## How it was made
- `rough_h.py <out.glb>`: all pieces, each one belongs to ONE joint of `sports/models/rob2` (names and places at rest from `blender/rob/rob_model.py`). Nodes `1V:Head` = design 1, VOLT, joint Head; `1:face-happy` = eyes (soft, box, bold, happy, wink, star, wow).
- `see_h.py` = quick pictures without a browser. `page_h.html` + `scenes_h.js` + `sheet-steps.js` = the sheet: Coder 3's future.js, Rob moved by Coder 5's figs.js and acting.js, the new shells hang on his joints. So every pose on the sheet is a pose of Rob's skeleton; no joint was moved.

## For the code (Coder 3, Coder 5)
- **The line round the whole figure** is a bigger skin drawn inside out in the hero's colour, 13 mm, never thinner than 1.5 dots of the screen, only outside of the figure. It needs the stencil buffer (`stencil: true` in the renderer). Without stencil it should also work, then inner edges get lines too (not tried). It costs the triangles of the figure two more times (stencil pass + skin), so it should take the middle or far form.
- **White stays white**: the shells shine a little by themselves (`self: 1.24`), otherwise they are grey-lilac in the shade, and in the game one sees them from the shaded side.

## Known faults of the rough pieces
- 10,900 to 12,400 triangles each (rough, near form only). The fine ones: 7,000 / 3,000 / 900.
- The head is about 36 % of the height, not 40, and its top is at 1.69 m in the game (Rob: 1.60; the ring of PIX in design 1 goes up to 1.90): the shoulders stand at 1.12 of 1.7, so a bigger head can only grow upwards or sinks into them.
- The head is wider than Rob's (0.67 to 0.73 instead of 0.52): moves that bring a hand to the head or the ear, the hug and the tray over the head must be looked at with the new head. Not checked.
- The line has small teeth where shells end with a hard edge.
- Not checked: Low, the running game, gadgets in the hand, seats in the van, the asset check.
