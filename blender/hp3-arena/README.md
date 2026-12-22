# Night arena, look pictures (Blender H)
arena.py builds everything from COURSE.json (folder in $HP3 or the shared notes), shot.py puts Foxino and the camera in, night_look.cjs draws it (no graphics card).
1. `blender -b -P fox_dump.py -- ...` (see its head) writes fox.npz; `text_mesh.py` writes text.npz for the side picture.
2. `bash go.sh hero build W=780 H=1688 ss=3 grey=1`, then `bash go.sh side W=3000 H=1500 ss=2`.
views.py = cameras and lights. toy_lib.py is Blender C's, ex_lib.py Blender B's (copies).

# The pieces (kit)
1. `bash kit.sh build` -> full kit in the lane temp folder; `kit_qa.py` (in Blender, see its head) checks it against the course; `node kit_pack.cjs <kit folder> <gltfpack> <models/hp3>` packs it.
2. `bash kit.sh look ride` = a picture; `node kit_sim.cjs right 2600` = the real game with the arena in Node (no render token); `node kit_game.cjs 5288` = the same in a browser.
Hand-over: ARENA-KIT.md in the shared notes (halfpipe3/h).

# The second kit (big air, finish)
`bash big.sh` builds and packs it (kit_big.py -> arena-big.glb/.json). `LENS=<file.json> node kit_sim.cjs right 2600` writes the places of the real lens, `kit_big_qa.py -- <full glb> <json> <lens.json>` checks the pieces from there.
kit_patch.cjs = the lines the game still needs; kit_sim.cjs and kit_game.cjs put them in while testing.
