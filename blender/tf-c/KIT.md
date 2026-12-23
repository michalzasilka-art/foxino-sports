# THE PLATFORM KIT (Blender C, tf/c)

`tinyteam2/models/kit.glb` (packed, needs the MeshoptDecoder like the other models) and `kit.json` (triangles and box of every piece). Built by `blender/tf-c/go.sh` with plain Python, no Blender needed.

## Axes and grid
Metres, y up, the player comes from -z and walks to +z, **+x is on their LEFT** (as in the diner map). Pivot of every floor piece = middle of its TOP (y 0). Floors are 0.7 m thick (body to -0.58, engines and lamps a little lower). Pieces are exactly on the grid: put them side by side, no gap, no overlap.

## Materials (names as `fit()` in future.js reads them)
F_Shell, F_Colour (the planet's strong colour), F_Dark, F_Metal, F_Matt (**the ground they walk on**, always own material, looks straight up), F_Glass (window in the floor, bubble of the cage) and light: F_Use = turquoise, F_Way = yellow arrows and lines of the slides, F_Glow = light without a meaning: the line round tiles, lamps, engines (the game colours it).
- **COLOR_0 is only a grey (dark corners), the colour is in the material.** So: `material(kind, { color, vertexColors: true })` = colour x grey, and a planet changes its colour in one place. (Today's `fit()` drops the material's colour as soon as there are vertex colours: then everything would be white. One line: `color: c ?? (k === 'colour' && o.colour != null ? o.colour : q.material.color.getHex()), vertexColors: !!q.geometry.attributes.color && c == null`.)
- Light: `uv.x` = metres along the line (runs on round the whole piece), `uv.y` = 0..1 across. So a light can run along it.
- A piece has up to 5 materials = 5 drawings. For many copies: write the kind into one number per corner (your `aK`) and make one geometry of it, then one InstancedMesh per piece.
- With several materials GLTFLoader makes a Group of the node's name; every node name is there only once.

## Which floor piece when
- **A platform of any size**: `floor-mid / -edge / -corner / -inner` in 4 m and 2 m. One line of light runs round the whole platform. edge: its outer side is at -z. corner: outer sides at -z and -x. inner: only its point at -x, -z is outside (for L forms). Turn them by 90 degrees. Outer edge = exactly the grid line. Hang one or two `engine` (3 m wide) under the middle: same pivot height as the tile.
- **Special plates 2 x 2** inside a platform (instead of a floor-mid-2): `floor-fan-2` (child `-blades` turns about y), `floor-hatch-2` (child `-lid`, pivot = its hinge, turns about x), `floor-window-2` (child `-glass`; one sees space below), `floor-arrow-2` (child `-way`: arrows to +z).
- **Single floating tiles**: `tile-1/2/4`, `round-1/2/4`, `long-1x2/1x4/2x4` (x by z), each with its own line, lamps, engine. If four of them meet in a point, put a `stud` there.
- **Ways**: `path-1/2/4` (that wide, 4 m long along z) and `ramp-2/4` (4 m long, 1.3 m up to +z = 18 degrees; two ramps = one floor of 2.6). Open at both ends: join them to a STRAIGHT edge, not to a round corner.
- **Slides** (half pipe, 4 m wide, channel bottom = pivot height, come in at z -2): `slide` flat · `slide-down` 1.3 m down, soft at both ends, y = -1.3 (3t² - 2t³) · one long slide = `slide-top` (0.65 down, y = -0.65 t²), then as many `slide-slope` (1.3 down, straight) as you like, then `slide-bottom` (0.65 down, y = -0.65 t (2 - t)); t = 0..1 along z. Floor 2 to floor 0 = top + 3 slopes + bottom = 20 m · curves of 4 m radius: `slide-left`, `slide-right` flat, `slide-down-left`, `slide-down-right` 1.3 m down (soft at both ends): out at (+4 left / -4 right, 0 or -1.3, 2). Child `-line` = the line of light on the bottom. The cut of the channel: middle flat to x ±0.6, then a quarter circle of 1.1 m.

## Things (pivot on the floor, front to -z)
| piece | moving child | how |
|---|---|---|
| button | button-cap | push down in y, 0 to -0.16 |
| lever | lever-arm | turn about x, -35 to +35 degrees |
| wheel | wheel-turn | turn about z |
| spring | spring-coil, spring-top | coil: scale y (1 = rest); top: y = 0.10 + 0.52 x scale |
| pipe-valve | pipe-valve-wheel | turn about y |
| handle | none | the hoop is what the glove catches: middle at y 0.4 |
| cage | cage-bubble | inside 0.9 m free, floor of the bubble at y 0.17 |
| sign | sign-face, sign-face-back | picture with uv 0..1 (1.0 x 0.58 m) |
| lamp | none | floats, pivot in its middle |
| nut | none | pivot in its middle, turn about y |

Railing along x: `rail-1/2/4` (middle of the piece), `rail-bend` (pivot = the corner of the two lines, goes out to +x and to +z, half a metre each), `rail-end` (pivot = the joint, goes to +x). Pipes along z, pivot in the axis, radius 0.25, flanges 0.325: `pipe-1/2/4`, `pipe-bend` (in at z -0.5, out at x +0.5), `pipe-end` (pivot = the joint, dome to +z), `pipe-mouth` (opening at z +0.5), `pipe-valve` (1 m).

## THE WORD GATE (`gate`, 8 x 1 m, 3.55 m high)
Three round doors, 2 m wide, middles at x **+2.5 (door 1, left), 0 (door 2), -2.5 (door 3)**; front to -z, step in front to z -1.55. Hall of the door: z -0.48 to 0.48. Free opening: circle of 1.0 m radius with its middle at y 0.92.
| node | pivot | what it does |
|---|---|---|
| gate-door-N-upper, gate-door-N-lower | middle of the door on the floor | the two eyelids. Shapes: `open` 0..1 (away into the ring), `squeeze` 0..1 (pressed together, folded). Set both lids the same. Rest = sleeping smile |
| gate-sign-N | neck, y 2.52 | shake (y), nod (x), tilt (z), hop |
| gate-word-N, gate-word-N-back | with the sign | glass for the word, uv 0..1, 2.0 x 0.62 m, front and back |
| gate-stalk-1, -2 | foot of the stalk, x +1.25 / -1.25, y 1.70 | swing about x and z, scale y a little |
| gate-eye-1, -2 | middle of the eyeball | look about: y ±60, x ±35 degrees |
| gate-eye-N-upper | same | lid of the eye, turns about x: 0 = open, -30 = cross, -60 = shut |
| gate-eye-N-lower | same | turns about x: 0 = open, +22 = happy (pushed up from below), +26 = shut together with the upper one |
| gate-way | - | yellow arrows on the step |

Doors have their own materials `F_Colour-1`, `-2`, `-3` (red, yellow, blue). When the words are colours give all three the same neutral colour. `gate-far` has the same names with `gate-far-` (door lids with both shapes, words), no stalk nodes.

## All pieces
| piece | near | far | size x, y, z |
|---|---|---|---|
| tile-1 | 418 | 28 | 1.00 x 0.61 x 1.00 |
| tile-2 | 507 | 60 | 2.00 x 0.66 x 2.00 |
| tile-4 | 515 | 60 | 4.00 x 0.72 x 4.00 |
| round-1 | 396 | 64 | 1.00 x 0.61 x 0.97 |
| round-2 | 602 | 64 | 2.00 x 0.66 x 2.00 |
| round-4 | 721 | 80 | 4.00 x 0.72 x 4.00 |
| long-1x2 | 534 | 28 | 1.00 x 0.61 x 2.00 |
| long-1x4 | 538 | 28 | 1.00 x 0.61 x 4.00 |
| long-2x4 | 566 | 60 | 2.00 x 0.66 x 4.00 |
| floor-mid-2 | 12 | - | 2.00 x 0.58 x 2.00 |
| floor-edge-2 | 72 | 20 | 2.00 x 0.58 x 2.00 |
| floor-corner-2 | 154 | 40 | 2.00 x 0.58 x 2.00 |
| floor-inner-2 | 96 | 24 | 2.00 x 0.58 x 2.00 |
| floor-mid-4 | 12 | - | 4.00 x 0.58 x 4.00 |
| floor-edge-4 | 74 | 20 | 4.00 x 0.58 x 4.00 |
| floor-corner-4 | 224 | 40 | 4.00 x 0.58 x 4.00 |
| floor-inner-4 | 96 | 24 | 4.00 x 0.58 x 4.00 |
| floor-fan-2 | 744 | - | 2.00 x 0.59 x 2.00 |
| floor-hatch-2 | 884 | - | 2.00 x 0.67 x 2.00 |
| floor-window-2 | 428 | - | 2.00 x 0.59 x 2.00 |
| floor-arrow-2 | 134 | - | 2.00 x 0.59 x 2.00 |
| path-1 | 136 | 28 | 1.00 x 0.58 x 4.00 |
| path-2 | 136 | 28 | 2.00 x 0.58 x 4.00 |
| path-4 | 136 | 28 | 4.00 x 0.58 x 4.00 |
| ramp-2 | 148 | 28 | 2.00 x 1.88 x 4.00 |
| ramp-4 | 148 | 28 | 4.00 x 1.88 x 4.00 |
| stud | 60 | - | 0.48 x 0.30 x 0.46 |
| engine | 198 | 30 | 2.80 x 0.21 x 2.76 |
| slide | 102 | 60 | 4.00 x 1.66 x 4.00 |
| slide-down | 480 | 156 | 4.00 x 2.96 x 4.00 |
| slide-top | 318 | 92 | 4.00 x 2.31 x 4.00 |
| slide-slope | 102 | 60 | 4.00 x 2.96 x 4.00 |
| slide-bottom | 318 | 92 | 4.00 x 2.31 x 4.00 |
| slide-left | 534 | 156 | 6.00 x 1.66 x 6.00 |
| slide-right | 534 | 156 | 6.00 x 1.66 x 6.00 |
| slide-down-left | 534 | 156 | 6.00 x 2.96 x 6.00 |
| slide-down-right | 534 | 156 | 6.00 x 2.96 x 6.00 |
| rail-1 | 104 | 26 | 1.00 x 1.02 x 0.26 |
| rail-2 | 160 | 34 | 2.00 x 1.02 x 0.26 |
| rail-4 | 272 | 50 | 4.00 x 1.02 x 0.26 |
| rail-bend | 244 | 40 | 0.57 x 1.02 x 0.57 |
| rail-end | 180 | 42 | 0.57 x 1.02 x 0.30 |
| pipe-1 | 144 | 20 | 0.65 x 0.65 x 1.00 |
| pipe-2 | 144 | 20 | 0.65 x 0.65 x 2.00 |
| pipe-4 | 144 | 20 | 0.65 x 0.65 x 4.00 |
| pipe-bend | 240 | 32 | 0.82 x 0.65 x 0.82 |
| pipe-end | 168 | 30 | 0.65 x 0.65 x 0.50 |
| pipe-mouth | 270 | 42 | 0.82 x 0.84 x 1.00 |
| pipe-valve | 538 | 104 | 0.70 x 0.92 x 1.00 |
| button | 380 | 72 | 1.60 x 0.39 x 1.60 |
| lever | 254 | 124 | 0.62 x 1.20 x 0.86 |
| wheel | 698 | 199 | 1.17 x 1.47 x 0.73 |
| handle | 324 | 90 | 0.86 x 0.70 x 0.78 |
| spring | 652 | 268 | 1.36 x 0.75 x 1.34 |
| lamp | 456 | 28 | 0.96 x 0.70 x 0.94 |
| sign | 230 | 102 | 1.10 x 1.62 x 0.46 |
| nut | 72 | 48 | 0.48 x 0.56 x 0.16 |
| cage | 758 | 211 | 1.00 x 1.41 x 1.03 |
| gate | 3734 | 866 | 8.00 x 3.55 x 2.50 |
