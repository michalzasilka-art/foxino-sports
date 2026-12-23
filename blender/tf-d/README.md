# TINY TEAM 2: the flying van, the small planets, the Nest (Blender D)
Made by script (numpy, Blender's own python; no Blender window). x = to his LEFT, y up, z ahead, metres of the game (Foxino 1.55, Rob 1.6). Five materials with the names of `future.js`: `F_Shell`, `F_Colour`, `F_Dark`, `F_Metal`, `F_Glow` (colours are in the vertices), and `F_Glass` only on the van.

    python van.py <out>            python planets.py <out>            node pack.cjs <out> van planets       (→ tinyteam2/models/)
    blender -b --factory-startup -P qa.py -- <out>/van.glb        blender-asset-qa for every root, then: does any lens see the back of a face?

`shape.py` tools (round bodies, turned things, tubes, plates that lie on a body, the GLB writer) · `vans.py` the three first designs of the sheet · `look/` a page for pictures with the real Foxino and Rob in the light of `future.js` (`day('diner')`, then `van.js`, `both.js`).

`tinyteam2/onemesh.js`: `oneMesh(gltf.scene)` instead of `fit(gltf.scene)` makes one drawing of every node (van 58 → 22, far van 41 → 18, planet 9 → 3, far planet 4 → 1); names, places and turns stay, the look too (the lamps are a little less bright).

## van.glb: a whale with wheels. Near 4,958 triangles, far 1,061
Ground = y 0, 2.6 m high, 3.1 m wide driving and 4.6 m flying, from z 1.7 to -3.7. Two trees in one file: `van` and `far_van` (the same names with `far_` in front; no door, lids, horn, seats). Show one of the two.

| node | what it does |
|---|---|
| `fold_FL`, `fold_FR`, `fold_BL`, `fold_BR` | driving 0, flying `rotation.z` = -PI/2 for the left ones, +PI/2 for the right ones: the wheel swings out and up, its hub looks down |
| `wheel_..` (in fold) | rolls round x |
| `jet_..` (in wheel, no mesh) | the middle of the ring of light in the hub; the jet blows along the van's -y when it is folded (in the node: +x left, -x right). Ring radius 0.32 |
| `tail_1` > `tail_2` > `tail_3` > `propeller` | the tail wags with `rotateY` (up to 0.35 each is without a gap), up and down with `rotateX`; the propeller turns round its z |
| `smile` | a line of light on the mouth; `scale.y` 1 = smile, 1.2 = laugh, 0.2 = straight, -1 = sad |
| `lamp_L`, `lamp_R` > `lid_L`, `lid_R` | lamps = eyes. The lids turn round x: 0.5 more = sleepy, 1.1 more = shut (blink), 0.6 less = wide open |
| `horn` | squash it when they honk. `blow` (no mesh) = the hole on top: a whale blows (sparkles, a heart) |
| `door` | left side, hinge ahead: `rotation.y` 0 to -1.2 |
| `luggage` | hop, squash |
| `seat_fox`, `seat_rob` (no mesh) | the place for `pose = 'sit'` of figs.js (`pos` = this point) |

`tail_..`, `lamp_..`, `lid_..`, `luggage`, `horn`, `propeller` already have a turn of their own: multiply yours onto it (`rotateY(…)`, or keep the first quaternion).

## planets.glb: planet 1, SPACE DINER. Near 2,486 triangles, far 500
The middle of the ball is the origin, ball 9 m, the side one flies to = +z. `Diner` (`Diner_body`, `Diner_tray`, `Diner_ring` = drifting food, turns round its own y with `rotateY`, `Diner_land` = the place on the tray where the van stands, no mesh) and `Diner_far` (one mesh).

## Checks
van: asset QA passes, near and far, driving, flying and with a bent tail. planets: QA says "floating" for the drifting food, that is meant.
