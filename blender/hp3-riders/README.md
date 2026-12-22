# Riders of the extreme Halfpipe (Blender E, branch hp3/e)

Finished, 22 Dec 2026: Foxino and the three rivals with 42 clips each. How the game uses them: `RIDERS-USE.md`. The first sheet: `preview/extreme-1.png`.

## Build and check

Blender's own Python (numpy), no window, no render queue, about 6 minutes for all four:

    python hr_pack.py <out>/foxino-hp3.glb [clip,clip]          # shipped body byte for byte + gear + clips
    python hr_rival.py <out folder> [rob,bear,hare] [clip,clip]
    python hr_verify.py <foxino-snowrider.glb> <foxino-hp3.glb>  # proof: the body is the shipped one
    node hr_mix.mjs <rider.glb>                                  # real three.js mixer + boots.js: boots, joints, 500 mixes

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
| hr_board.py, hr_gear.py | board (colours in `LOOK`), helmet, goggles, knee guards |
| hr_rival.py | Rob, Bruno, Holly: bodies from the jet ski files, bindings, goggles, boots, neck warmer; `FIT` = how a pose is fitted to them |
| hr_pack.py, hr_verify.py, hr_mix.mjs, hr_qa.py | writes and checks the files |
| view.html, shoot.cjs | pictures in the game's own toy material |
| hr_sheet.py, label.ps1 | the first sheet |

## Numbers

- File frame: +X nose of the board, +Z toes, +Y up; the game scales by the height. Regular stance, left foot in front.
- Ankles at x ±0.185, feet turned +20 / −10 degrees. Toe side = right turn, heel side = left turn.
- `turn[0]` + = to the left = frontside. `tilt` leans him against the world, `cone` slants the axis of a cork.
- No joint of arms and legs turns more than about 37 degrees in one frame; clips meet within 11 mm.
- Rivals (`FIT`): short legs and bellies: hips are lifted off the board (`fold`), knees point outwards from the board, Rob's hips follow the board by 35 %.

## Known

- Shipped body: about 260 points of the boot buckles hang on the thigh bone and float at the knee when he bends; the knee guards hide them. A zipper pull on the left trouser pocket stands 1 cm off him (2.5 cm when he cheers).
- Heel-side carve of Foxino: the rear hand stays 12 cm (file size) over the snow.
