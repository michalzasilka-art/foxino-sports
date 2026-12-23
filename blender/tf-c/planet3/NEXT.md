# Planet 3, CARGO MOON: where the fine kit stands (23 Dec 2026, in the evening; goes on after the lead's word on 24 Dec)
Decided by the lead: A, THE FOLDING BOX, is the level; B, THE PARCEL MOON, is the first picture from the van and the last one (the lid opens, all parcels fly home).

## Done, but nobody has looked at it yet
`build_cg.py <out.glb> <out.json>` builds 64 pieces, 100 nodes without an error (cg_lib, cg_box, cg_parcels, cg_machines, cg_moon). No picture, no check, nothing packed, nothing in tinyteam2/models.

## Wishes of the lead for the fine kit
1. Calm: a clear road of 5 m on each side along the tape; big parcels with smooth clean sides as platforms; small ones in heaps at the edges and in the fold; strong colours and picture signs only on the parcels of the task.
2. A space future: a few pearl machines (sorting belts, gates of light, glowing tape, cranes on rails).
3. English = places (under, behind, between, in, on, next to): an open box, a shelf, a table, two boxes with a gap. "Under" and "on" are true in the half of the one who looks for it.
4. The fold takes 2 to 3 seconds, both stand, the horizon stays calm, never more than 45 degrees.
5. At most six kinds of parcels in three sizes, one instanced drawing for each; under 120 drawings in one view; 25,000 triangles of the kit in High, 14,000 in Low.
Coder 1 builds the level. A test with moving figures on the turned halves comes before that.

## Decisions
- The whole sheet has ONE angle, no twisted pieces. At a word gate the box goes back to flat, so both read it upright.
- `tinyteam2/fold.js` in the form Coder 2 asked for: `F.k` 0 to 1, `F.mat(1)` and `F.mat(-1)` always the same two Matrix4, right after `F.update(dt)`. The core turns lens, figures, round shadows, carried things and words with it, also the change at x = 0.
- Pieces go through `K.add` of kit.js (one drawing per kind). kit.js only knows yaw, so fold.js writes the turned matrix into the handle (`h.m`, `h.in`) and sets `h.x, h.y, h.z` to the turned place for near / far. `K.at` needs the flat places.
- Pieces of a side are built for the left side; turned by 180 degrees they are the right side. `edge` / `edge-r` are the open ends.
- The body of a parcel is the material "colour": every copy gets its own colour with `color`.
- The sky turns with each lens: its shader only uses viewMatrix, so it needs one more uniform, set in `onBeforeRender`. Angle from `cam.userData.turn` if it is there, else from the lens.
- `cargo.json` has `spots` for the place things (in, on, under …).

## Next
Look at all pieces, repair, `check` and `same_plane`, Blender asset check, go_cg.sh with pack, fold.js, test page with walking figures (shadows on both sides), measure High and Low and the drawings, guide CARGO.md, pictures, commit, tell the lead, Coder 1 and Coder 2.
