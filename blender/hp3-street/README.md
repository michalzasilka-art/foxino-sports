# The village street, small things beside the run (Blender D)

Part 3 of the Extreme Halfpipe, s 586 to 878: dry stone walls, plank and cross fences, wood piles under small roofs, hay barns, drying racks, cut snow banks, barrels, a well, skis, a ladder, two village gates and lamps on wires over the street. They stand 0.15 to 1.5 m beside the run. The houses, the church, the train, the lanterns and the sledges are Blender G's and stay as they are.

## Into the game

```js
import { addStreet } from './hp3street.js?v=1';
await addStreet(E, T, W, { low: LOW, shade: SH });      // once, after makeWorld() and addRavine()
```

It loads `models/hp3/hp3-small.glb` (286 KB, eight stretches, each with a light sister) and

- takes away the simple walls and fences of `hp3world.js` (`Walls_` and `WallSnow_` 592, 672, 762, 846),
- takes 22 spruces and 2 lanterns of the field away where a piece stands,
- adds the posts and piles to `W.solids` and, with `shade`, their shadows and the pools of light under the lamps.

## Files

| file | what it does |
|---|---|
| `street.py` | the plan of the street (`STREET`, `MORE`): kind, side, from s, to s, metres from the edge. Builds the GLB and `street.json` |
| `st_parts.py` | the pieces: `wall`, `cross_fence`, `plank_fence`, `woodpile`, `bank`, `trough`, `barrel`, `skis`, `ladder`, `string`, `masts`, `gate`, `stadel`, `rack` |
| `st_lib.py` | colours, the height of the drawn snow, small shapes, the check against the course |
| `pack.cjs` | gltfpack, and the places into `hp3street.js` |

`blender -b --factory-startup -P street.py -- <out>`, then `node pack.cjs <out>`.

## Measured (the real game in Node, hp3/c4 b444dba with the ravine, every 3 m, both rides)

- Triangles: all eight stretches 20,313 near and 5,832 far. In one picture at most 9,108. The simple walls and fences they replace were up to 5,456.
- Village and street together: at most 23,073 (limit 24,000). On Low 13,783.
- Whole picture between s 586 and 924: at most 57,995 (all right), 60,900 (all wrong). On Low 45,933.
- Draw calls: at most 87 there; the most on the whole run stays 94.
- Nothing stands between him and the lens, on both rides. No NaN.
- Asset check: no flicker in any stretch but one patch of 0.01 m² under a barrier's snow; the loose parts it names are posts that stand in the snow, snow caps and logs. No pictures on the pieces, only colours on the corners.
- Seen from the real lens, 0.4 to 0.5 % of the points on the pieces are the back of a face, all of them small slits.

Not measured: the browser, a phone, the frame rate.

## Good to know

- In the bends the snow at the outer edge lies up to 2 m higher than the line. Small things there are hidden or look down on him; the tall ones and the lamps carry the picture.
- The lens sees things beside the run only 11 to 30 m ahead, so the near versions are drawn up to 30 m (16 m on Low).
- The gates have 5.0 m of free height, as the lens and the flights need.
- The rocks of the ravine now end at s 594.5: the last ones stood where Blender G's house at s 600 and the first pieces of the street stand.
