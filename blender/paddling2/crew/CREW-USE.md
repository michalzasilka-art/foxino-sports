# Crews and paddles of the new Paddling (Blender A)
Files: `sports/snow/models/paddling2/crew.glb` (263 KB, meshopt) and `paddle.glb` (17 KB, meshopt). No textures, vertex colours, one material (`M_Toy`).

## crew.glb
One skeleton for all (`Hips … HandR`, places as in PLAN-FOR-D.md, no turn or size on the bones), 22 skinned figures under the node `Crews`:

| near | triangles | far (from 20 m) | triangles |
|---|---|---|---|
| `Crew_fox_a` boy, white headband | 1,110 | `Crew_fox_a_far` | 311 |
| `Crew_fox_b` girl, visor, ponytail | 1,157 | `Crew_fox_b_far` | 311 |
| `Crew_fox_d` drummer, captain's cap | 1,118 | `Crew_fox_d_far` | 297 |
| `Crew_bear`, `Crew_bear_d` | 1,092, 1,090 | `…_far` | 291, 305 |
| `Crew_hare`, `Crew_hare_d` | 1,040, 1,066 | `…_far` | 261, 291 |
| `Crew_rob`, `Crew_rob_d` | 1,320, 1,343 | `…_far` | 350, 353 |
| `Crew_owl`, `Crew_owl_d` | 1,042, 1,084 | `…_far` | 268, 309 |

All five crews near = 41k triangles, all far = 11k; so on Low only his own crew and the one beside him should be near.
The fist is round the hand bone: a shaft that goes through `HandL` / `HandR` lies in the fist.

Second round (after Blender E's look): shorts under the vest in one colour with the thighs (no torn edge at the hips), wider shoulders, short sleeves with fur below, a thin ponytail with a bend and a second strand, far robots with upright eyes, a smile and a dark arm band. Names, bones and hands as before.

## paddle.glb
`Paddle_fox`, `_bear`, `_hare`, `_rob`, `_owl` (122 triangles each): origin = top of the T-grip, shaft straight down (−y), 1.60 long, blade flat to ±z, grip along x. `Stick` (78): origin = its grip end, it points UP (+y), 0.34 long; the drummer's hand sits at y 0.05.

## Make them again
```
python pc_crew.py out/crew.glb [names]        # numpy only; LOOK=sheet.png SIZE=420 draws every figure from six sides
python pc_paddle.py out/paddle.glb
python pc_flat.py [names]                     # parts that lie flat on each other
blender -b --factory-startup -P pc_qa.py -- <blender-asset-qa/scripts> out/crew.glb [names]
node <gltfpack>/cli.js -i out/crew.glb -o sports/snow/models/paddling2/crew.glb -cc -kn -km -vp 16 -vn 10 -vc 10
node pose.mjs …   then  python pc_bend.py …   # one figure in every pose of pd2row.js
node fleet.mjs …  then  python pc_fleet.py …  # all five boats, crews and paddles, put together by pd2kit.js + pd2row.js, from the race lens
```

## Foxino's life vest (foxvest.glb)
- `sports/snow/models/paddling2/foxvest.glb`: 1,114 triangles (110 of them a lining, so that no water shows through the arm hole), one mesh, vertex colours, `JOINTS_0`/`WEIGHTS_0` with the numbers of the body's own skeleton, no skin: bind it like foxgear.glb. No headband in it.
- For the shipped body `penalty/models/foxino-football.glb` (unchanged). Made by `foxvest.py <body.glb> <out.glb>`.
- Check in all poses of the game's rower: `foxpose.mjs` (poses), `foxfit.py` (does the shirt poke through?), `foxlook.py` (pictures). Result: nothing visible in 13 poses, including 35 degrees forward with 25 degrees turn and both arms straight up.
