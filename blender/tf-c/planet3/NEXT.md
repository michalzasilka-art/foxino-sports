# Planet 3, CARGO MOON: where the kit stands (24 Dec 2026)
Decided by the lead: A, THE FOLDING BOX, is the level; B, THE PARCEL MOON, is the first picture from the van and the last one (the lid opens, all parcels fly home).

**The kit is finished.** How to use it, all pieces, nodes, axes, sizes, grips: `PARCELS.md`. Pictures: notes `tinyteam/future/c/planet3/2-folding.jpg`, `3-pieces.jpg`, `4-first-and-last.jpg`.

## Build
`bash go_cg.sh <work folder>`: build, checks (gaps, joints, one plane, grips), packing into `tinyteam2/models/parcels.glb` + `parcels.json`, table in `PARCELS.md` (from `PARCELS-head.md`). Test page: `page.html` + `server.cjs`.

## Checks
- My own (`check_cg.py`, `same_plane.py`): 0 wrong. No gap at the hinges (900 rays, five folds), none in the closed carton (6,000 rays), nothing flickers. 16 places in one plane are left under the flat carton, same colour, on the ground: nobody sees them.
- Blender asset check (`qa.py`, 74 pieces, result in the notes: `asset-check.json`): **no piece passes it without a remark.** All remarks were read and accepted: no UV map or UV on one point (the kit has no pictures on it), light strips and signs that float a few mm to cm over their surface, double points at hard edges and colour borders, pieces that do not stand on the ground on purpose. It found no normals the wrong way, no broken edges and no flicker.

## For the others
- Coder 1 builds the level. `layout` in `cg_scenes.js` is an example to copy from, fuller than a room should be.
- Coder 2: `fold.js` in the agreed form (`F.k`, `F.mat(1)`, `F.mat(-1)`, always the same matrices, right after `F.update(dt)`).
- Coder 3: `fold.js` belongs into `shared/future/`; `blender/tf-c/out/kit.glb` + `kit.json` replace `tinyteam2/models/kit.*` (only the far form of the gate is new: 1,310 -> 804 triangles).

## Not done
- No level, no sounds, no words, no game rules: only pieces and the sheet.
- Never run on a real phone or tablet, and not inside the game: only on the test page.
- Crossing x = 0 while the sheet is folded, and two heroes at one `parcel-l` while it is folded, are not tested.
- `rough.py`, `scenes.js`, `page-start.js`, `IDEAS.md` belong to the two first ideas.
