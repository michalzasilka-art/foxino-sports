# Riders of the extreme Halfpipe (Blender E, branch hp3/e)

State, 22 Dec 2026: ONE sheet for the lead's yes (`preview/extreme-1.png`). No GLB and no clip is exported yet.

## Make the pictures

Blender's own Python, no window, no render queue:

    python hr_sheet.py <out folder> draft     # half size, about 45 s
    python hr_sheet.py <out folder>           # full size
    python hr_sheet.py <out folder> check     # true phone picture, grey, black shapes
    label.ps1 <picture> <out folder>/labels.json <picture with captions>

## Files

| file | what |
|---|---|
| hr_rig.py | reads and writes the rider GLB (from Blender A's jr_rig.py) |
| hr_look.py | the picture tool: numpy, back sides drawn magenta with `back='show'` |
| hr_pose.py | feet locked on the board, hands to targets, hips held inside the reach of the legs |
| hr_moves.py | all poses, the double cork (`CORK`, 1.90 s), the slam (`SLAM`, 2.0 s) |
| hr_board.py, hr_gear.py | board; open helmet, goggles, knee guards |
| hr_draft.py, hr_sheet.py | the rider with his gear; the sheet |

## Numbers

- File frame: +X nose of the board, +Z toes, +Y up; the game scales by 1.333. Regular stance, left foot in front.
- Ankles at x ±0.185 (before ±0.15), feet turned +20 / −10 degrees.
- Toe side = right turn, 54 degrees on the edge. Heel side = left turn, 52 degrees.
- Double cork 1080: 720 degrees round a slanted axis plus 360 round himself. The question is open in `CORK_HANG` = 0.42 .. 0.70 s, the game stretches it. From 0.70 s to the landing it is 0.95 s; Coder 5 promises at least 1.15 s after a right answer, so the end gets longer or slower.
- Slam: on his feet at 1.68 s, riding at 2.0 s.
- Triangles: body 7,863 (shipped, not touched), board 675, gear 1,152.

## Known, not done

- Shipped body: about 260 points of the boot buckles hang 96 to 99 % on the thigh bone and float at the knee when he bends. The knee guards hide them; in the hard heel-side carve a little still shows.
- Heel-side carve: the rear hand stays 12 cm (file size) over the snow.
- Not run yet: asset QA, the inside-out check, the game's own shader, clips at 60 pictures a second.
