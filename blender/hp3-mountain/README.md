# The summit picture (Blender F, part 1 of HALFPIPE EXTREME)

The picture that got the yes. **The models for the game are in [PIECES-F.md](PIECES-F.md).**

- `previews/summit.png` the 45 degree face from the low game camera: 1.6 m high, 4.5 m behind him, 65 degrees upright, 780 x 1688
- `previews/summit-grey.png` the same in grey
- `previews/summit-side.png` from his right, looking level across the slope: the edge of the snow runs at 45 degrees
- `previews/summit-check.png` picture, grey, 64 pixels wide, layers of grey

## What is real and what is a stand-in

| In the picture | Is |
|---|---|
| Rocks, cracked snow, slabs, blocks | shapes built in Blender from volumes, with smooth normals and colour in the points |
| Avalanche cloud, his spray, dust | painted by the picture maker, to show the look. Coder 3 makes the real cloud |
| Valley and far peaks | 686,000 triangles, only for this picture. In the game: far.py, see PIECES-F.md |
| Foxino | today's `foxino-snowrider.glb`, clip `windup_spin` at 0.4 s, leaned 24 degrees |
| Light | the sums of `toykit.js`, plus four things it does not have: fill light on rock and snow, wind marks on the snow, a gold edge on his side towards the sun, haze by height |

The picture maker is `draw.cjs` (Node, no graphics card). In the game the picture can come out a little different.

The side picture leaves out the towers and the part of the avalanche beside him, and cuts the snow bank on the lens's side, so the slope can be seen.

## The sun must stand ahead of him

`previews/summit-game-sun.png` is the same scene with only the sun turned to the direction in Coder 3's LIGHTS.md, version 1: (0.84, y, -0.34), 17 degrees high, from his left and a little behind.

- Every slope steeper than about 39 degrees then turns away from the sun. The 45 degree face gets no direct light (0 = edge on, 1 = full: -0.05; in my picture 0.61).
- The whole face is violet, the gold edge on him is gone, and he nearly sinks into the shade.
- With the sun 17 degrees high, a direction from (0.91, y, 0.27) to (0.80, y, 0.53) lights the face (0.40 to 0.58) and keeps the look of summit.png.

**Settled with Coder 3 on 22 Dec 2026:** the evening sun of parts 1 and 2 is now (0.86, y, 0.42), 17 degrees high. The lead or Michal may still change it. `previews/summit-new-sun.png` shows my scene with it: 0.50 on the face, the look holds, only the light on top of the right rock is gone.

The cloud is Coder 3's, in code (`toysnow.js`), and it is in the game. Coder 5's PIECES.md says its blocks come with it and the crack is drawn by the code, so no avalanche pieces from here. Coder 3 had asked for crack edge, slabs and blocks: open until the lead says which.

**Room for the cloud (Coder 5, 22 Dec 2026).** s = metres along the course, measured from its middle:

- s 58 to 110, on his LEFT, 5 to 25 m: no tall rock. In summit.png the left tower stands 6.5 m from his line, so on this stretch it has to stand more than 25 m away and be much bigger to look the same.
- s 566 to 604, on his RIGHT, 5 to 21 m: the gorge must be open there. Its far wall starts behind 21 m.
- Looks back at s 44 to 60 and s 474 to 488: no tall rock that hides him or the cloud.

Try another sun: set `HP3_SUN` to "[x, y, z]" before face.py.

## Numbers

- Sun: from the left and ahead, 20 degrees high. Light 1.10 0.93 0.70, shade x 0.235 0.255 0.545, haze #9A92D2 (low) to #FFD39A (at the horizon)
- Rock #5E566C, dark #37325A, warm #75636C, worn edges #94858C. Snow #F7F3F0, in creases #A9A6DA, in the break #7F86CF, bottom #24246E
- Cloud, light to dark: #FFEEC6 #F2C3B0 #786DBD #352F80
- Grey (0 black, 1 white): right rock 0.14, avalanche 0.46, snow in front 0.46, valley 0.66
- He is 18 % of the picture's height because he crouches. The plan wants 20 to 24 %
- Triangles without far world and shadow bodies: about 79,000 (rocks and their snow 17,600, snow 30,800, slabs and blocks 21,100, spray bits 1,500, Foxino 8,100). COURSE-NOTES gives part 1 about 15,000 in view, so the game pieces must be much lighter: the ridden snow comes from the code, blocks become copies of a few shapes, far towers get light steps

## The style review and its five changes

1. The avalanche's crest broke up into dots and was as grey as the mountains. Now one solid leaning shape, darker shade, gold edge, lighter haze behind it.
2. The snow in front was the largest and brightest thing (grey 0.79). Now the shadow of the avalanche behind him lies on it (0.46) and the light is where he is.
3. Powder hid his board and his head stood against black rock. Now both are clear, the rock stands farther right, the sun draws a gold edge on him.
4. The right rock was one black mass with a brown stain. Now the stain is gone, the last sun lies on its top and its planes can be told apart.
5. The crumbs looked like scraps of paper and flew over him. Now they are rounder and fewer, and none is in front of him.

## Make it again (about 3 minutes, no render)

    blender -b --factory-startup -P rider.py -- <foxino-snowrider.glb> <folder> windup_spin:0.4:rider
    blender -b --factory-startup -P face.py -- <folder>
    node draw.cjs <folder> summit.png 780 1688 3 grey=1
    node draw.cjs <folder> summit-side.png 1500 1250 2 scene=side.json
    blender -b --factory-startup -P sheet.py -- <full path of summit.png> <full path of summit-check.png>
