# Riders of the extreme Halfpipe (Blender E, branch hp3/e)

Foxino is the shipped `foxino-snowrider.glb` with 42 new clips (Michal, 22 Dec 2026: "use the old foxino model"); the version with helmet, knee guards and new board is the git tag `hp3-riders-helmet`. The three rivals have their own boards and gear, 42 clips each. How the game uses them: `RIDERS-USE.md`. The first sheet: `preview/extreme-1.png`.

## Build and check

Blender's own Python (numpy), no window, no render queue, about 6 minutes for all four:

    python hr_pack.py <out>/foxino-hp3.glb [clip,clip]          # the shipped file + clips
    python hr_rival.py <out folder> [rob,bear,hare] [clip,clip]
    python hr_verify.py <foxino-snowrider.glb> <foxino-hp3.glb>  # proof: the shipped Foxino, byte for byte
    node hr_mix.mjs <rider.glb>                                  # real three.js mixer + boots.js: boots, joints, 500 mixes
    python hr_slim.py <rider.glb> <small.glb>                    # LAST STEP: a third of the size (meshopt, clips as one block; clips() in boots.js unpacks them)
    node hr_same.mjs <rider.glb> <small.glb>                     # proves that the small file is the same rider (meshes, face keys, picture, all clips)
    python hr_through.py <rider.glb>                             # goes any part of him through the board? (fingers round the edge in a grab are normal)
    python hr_solid.py <rival.glb> <rob|bear|hare> [all|clips] [old.glb]   # how many hand points are INSIDE the rival's own board, legs and soles under its base; with the old file beside it
    python hr_jerk.py <new.glb> <old.glb> [all|clips] [legs]      # does any arm (or leg) turn faster or jerk more than before?

With the heavy token:

    node shoot.cjs <out folder> <folder of toykit.js> "name=who=rob-hp3&sheet=ride&mood=alps-gold"
    blender -b --factory-startup -P hr_qa.py -- <blender-asset-qa/scripts> <file.glb> ...

## Files

| file | what |
|---|---|
| hr_rig.py | reads and writes a rider GLB |
| hr_look.py | picture tool (numpy); back sides magenta with `back='show'` |
| hr_pose.py | `Puppet`: feet locked on the board, hands to targets, hips inside the reach of the legs |
| hr_moves.py, hr_clips.py, hr_tricks.py | poses, riding and slams, air tricks and rails; `CLIPS` = (seconds, loop, pose at t, height of the lowest point) |
| hr_draft.py | `bake()`: a clip at 60 pictures a second; elbows and knees that would snap are led round |
| hr_board.py | the rivals' boards (colours in `LOOK`) |
| hr_gear.py | helmet, goggles, knee guards of the tagged version; not used now |
| hr_rival.py | Rob, Bruno, Holly: bodies from the jet ski files, bindings, goggles, boots, neck warmer; `FIT` = how a pose is fitted to them |
| hr_pack.py, hr_verify.py, hr_mix.mjs, hr_through.py, hr_qa.py, hr_slim.py, hr_same.mjs | writes and checks the files |
| view.html, shoot.cjs | pictures in the game's own toy material |
| hr_sheet.py, label.ps1 | the first sheet |

## Numbers

- File frame: +X nose of the board, +Z toes, +Y up; the game scales by the height. Regular stance, left foot in front.
- Foxino's ankles at x ±0.150, feet turned ±12 degrees, exactly in his old bindings. His board: 24 mm thick, 27 cm wide, its joint 12 mm over the base (`under`, `wider`, `reach` in hr_pose.py fit the poses to it; a hand that stops short of the edge gets the board pulled up to it). Toe side = right turn, heel side = left turn.
- `turn[0]` + = to the left = frontside. `tilt` leans him against the world, `cone` slants the axis of a cork.
- Clips meet within 11 mm. Arms turn at most about 30 degrees in one frame; in japan, stalefish, fs720 and bs540 the front thigh twists about 50 degrees round its own axis for one frame (looked at frame by frame: not visible).
- Rivals (`FIT`): short legs and bellies: hips are lifted off the board (`fold`), knees point outwards from the board, Rob's hips follow the board by 35 %.

## The rivals' hands and the board (23 Dec 2026, second edition)

- Grab: `RivalPuppet.hold()` lays the palm against the outside of the edge, knuckles at the base, thumb on the deck, fingers round under it. Before, the hand went straight on along the arm and right through the board (up to 83 mm of the game for Rob).
- Free hands (tuck, slam, on the way to the edge): `keepout()` lifts them over the deck or leads them round the edge.
- `bake()` asks a rider's `deep()`: a knee direction that puts the thigh under the board is not taken (Rob's Japan: 54 mm before, 0 now).
- Measured in the real game (`hr_game.js`: whole ride, clock by hand, seed 7), hand points inside the board on average in the tricks: Rob 10.0 before, 0.6 now; Bruno 9.1 before, 2.5 now. What is left of Bruno's comes from the life layer: `grip()` in hp3.js takes the board's long side for y (Foxino's file), the rivals' boards lie along x, so their hands are not held. With that line mended: Bruno 0.3.
- `hr_draft.bake()`: in a loop a hand that must keep off the board does so evenly (Bruno's tuck).
- Rob's picture is `rob-bright.jpg` (Blender A, 620db5df); every new bake takes it.
- `soles()`: Rob's heels hung on the shin with part of their weight and came out 10 mm under the base in every riding clip; now they hang on the foot, 21 mm over it. Only weights, 247 points; shape, joints and rest pose are the same.

## Known

- `buckles()` in hr_draft.py: 468 points of the shipped body hung on the wrong bone (boot buckles on the thigh, tabs and rivets on the foot, the left trouser button by 19 % on the hand) and floated in deep bends. They got the weights of the surface beside them; shape and rest pose are unchanged.
- Heel-side carve of Foxino: the rear hand stays 12 cm (file size) over the snow.

**The files in sports/snow/models/hp3 are the small ones** (hr_slim.py). hr_verify.py, hr_qa.py and hr_through.py read only full files: build them again with hr_pack.py / hr_rival.py, or take them from commit 335ccfc.
