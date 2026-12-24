# Planet 6, GIANT'S WORKSHOP: two ideas (Blender C, 24 Dec 2026)

Picture: `1-giants-workshop-two-ideas.jpg`. Everything in it is a rough piece in the light of our kit, not the fine model. Nothing has been tried in the game.

**The giant (the same in both ideas).** An old lamp maker of brass: green lampshade as a hat, round face, wide jaw, apron with a big pocket, striped stockings, work boots. Asleep, the shade hangs over his eyes. Awake, he **is** the lamp of the planet. In the pictures one boot is 26 m, standing he is 115 m. That is one number: for the level I would take three quarters of it (boot 19 m, sitting about 48 m high), else the climb gets long.

## A. THE LAMP CORD (he sits, both climb outside)
- **First picture:** two boot soles like two gates, one for each half of the screen. Behind them the belly goes up and down.
- **The way:** tread, laces, leg (each hero has an own leg), belly, pocket, shoulder, hat.
- **Place 1, the belly lift:** VOLT's jelly gives PIX a hold on the smooth brass. Only so can PIX blow at full strength into the snoring mouth. The giant breathes deep, the belly rises and lifts VOLT, who glues the next steps at the highest point.
- **Place 2, the dreaming hand:** PIX blows a feather, the sleeping hand follows it like a cat and carries VOLT to the shoulder. VOLT glues steps down for PIX.
- **The line between the screens is the cord of his lamp.** It swings slowly with his breath. At the end both jump on it: one is too light, two are enough. Click, the two pictures become one.
- **Last picture:** the lamp is on, he opens his eyes, holds both on his palm and waves.

## B. INSIDE AND OUTSIDE (he stands, one half of him is open)
- **First picture:** a tower. VOLT climbs outside, PIX in the rooms inside, always at the same height.
- **Place 1, the lungs:** PIX blows into the bellows, outside the chest rises, VOLT glues it before the air is gone.
- **Place 2, wheel and arm:** VOLT hears the words, PIX has the wheels. The right wheel swings the arm outside with VOLT on the hand.
- **The line is his skin,** with round windows where they see each other.
- **Last picture:** both stand behind his eyes, the lids go up, his own hand waves outside.

## The words (both ideas)
He talks in his sleep: "Turn the yellow wheel." "Push the green button." "Pull the pink lace." Only one of the two hears him, the other has the wheels, buttons and laces; then they change. A wrong one: he scratches himself or sneezes, a soft shake, nothing is lost. Red, blue and violet are never the answer (heroes, jelly).

## My advice: A, with one room from B
A shows the whole giant all the time, the goal hangs in the picture from the first second, every movement of his can be seen, and the end is the strongest: the line itself was the switch. In B PIX looks at room walls most of the time and forgets how big he is; it also needs more pieces and more triangles.
From B I would take **the lungs as one short surprise**: PIX flies in through the snoring mouth, and for this one place the line turns from the cord into his skin. It can be left out without a hole in the level. The weak side of A: the cord does little before the end, so the swinging has to be felt (each half gets a little wider and narrower by turns). It must be slow, about 4 seconds, or someone feels sick.

## Measures
| | A | A + the lungs | B |
|---|---|---|---|
| different pieces (giant, cord, 3 jelly steps, jelly bridge, feather, wheel, button, tools, lamps …) | about 16 | about 20 | about 26 |
| moving parts of the giant, each an own node | about 40 | about 42 | about 50 |
| guess for two lenses, High (limit 55,000) | 35,000 | 40,000 | 44,000 |
| guess for two lenses, Low (limit 30,000) | 17,000 | 20,000 | 23,000 |

Without the heroes; High with shadows, Low without (the game draws none there, says Coder 3). The guess is for the fine models: the giant in three parts (boots and legs, body and arms, head and hat), each with a far form, and only far forms in the shadow. The rough giant has 15,383 near and 4,219 far. Drawn whole and near everywhere, as in the pictures, the planet would need about 51,000 on High and 34,000 on Low, so the split is a must.

Moving in A: body (breath), heart lamp, head, jaw, hat, light, 2 eyes, 4 lids, 2 x (arm, forearm, hand, 3 fingers and thumb with 2 joints each), 2 x (thigh, shin, boot, apron flap).

## What the engine would need
1. Standing on something that breathes and turns (belly, hand): ground that belongs to a node.
2. A line that swings like a pendulum and is drawn as a cord (the moving, tilting line is there).
3. Both on the cord at the same time (as with the two-handed holds of planet 3), then one picture.

## Colours
Brass gold 0xf0a51c, darker 0xd07f1a; apron 0x5f8a68, pocket 0x86ab74; shade 0x3f7a58; boots 0x6a4560; ground 0xe2b777. Jelly violet 0x8b45f0, clear, with a light edge. Yellow seams = the way, turquoise rings = can be used. The matt green is where one walks: there the white heroes stand out best.
